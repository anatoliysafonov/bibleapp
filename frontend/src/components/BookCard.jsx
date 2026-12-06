function BookCard(props) {
    return(
        <div className={props.className}>
            <p>{props.book.name}</p>
            <p>{props.book.chapters_count} розділів</p>
            <p>{props.book.short_name}</p>
        </div>
    )
}

export default BookCard